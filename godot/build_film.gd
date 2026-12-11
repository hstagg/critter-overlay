extends Node
## --build-film=NAME[:SPEED]: a critter built from a blank page in the
## Critter Studio by a scripted pointer, for the builder speed-run clip
## (tools/film/cuts/builder-speedrun.json). Run with --film.
##
## Everything goes through the Studio's own controls. The pointer's moves,
## presses and keys are pushed into the Studio window as input events
## (Window.push_input), so the Studio does exactly what it does for a
## player's mouse: the hint cards, the tool rail, the handles, the colour
## swatches, Save. Only the first-time tips are marked seen first, as they
## would be for anyone who has opened the Studio before.
##
## The pointer moves like a person's: it eases out and in along a slight
## curve, takes longer over longer distances, and rests a moment on what it
## is about to click. The clip plays the build SPEED times faster (8 unless
## given), so every duration here is written as it should look in the clip
## and stretched by SPEED: the moves stay long enough on screen to look
## smooth. Its place on the screen goes into the film log every frame
## (main.gd film_extra), and edit.py draws the cursor there.
##
## Marks in the log for the cut to hang on: open (the Studio is up), saved
## (Keep pressed: from here on everything plays at normal speed), closed
## (the Studio is closed, the critter on the desk) and done. It quits on
## its own after the reveal.

const LP := preload("res://gui/studio/layers_panel.gd")
const Tools := preload("res://gui/studio/tools.gd")

var main: Node                       # main.gd
var st: Window                       # the Studio
var speed := 8.0
var pos := Vector2(-1, -1)           # the pointer, in screen px
var down := false
var rng := RandomNumberGenerator.new()
var misses := 0                      # steps that found nothing to act on


func start(arg: String) -> void:
	var build := arg.get_slice(":", 0)
	if ":" in arg:
		speed = maxf(1.0, float(arg.get_slice(":", 1)))
	rng.seed = 11
	if not has_method("_build_" + build):
		printerr("BUILD unknown build '%s'" % build)
		main._quit(1)
		return
	main.film_every = int(speed)
	main.settings.set_value("studio.tips_seen", true)
	await _wait(0.6, true)
	print("BUILD opening the Studio")
	main.open_studio()
	st = main.studio_win
	var area: Rect2 = main.area
	pos = area.get_center() + Vector2(area.size.x * 0.22, area.size.y * 0.3)
	_log()
	await _frames(2)
	main.film_extra["mark"] = "open"
	print("BUILD open")
	await call("_build_" + build)
	main.film_every = 1
	main.film_extra["mark"] = "saved"
	# The reveal, at normal speed: it walks on while the Studio is open;
	# then the Studio is closed and the desk is theirs.
	speed = 1.0
	await _wait(1.6)
	await _click(_tip("Close"))
	main.film_extra["mark"] = "closed"
	await _glide(pos + Vector2(170, 120), 0.9)
	await _wait(14.0 if build == "range" else 9.0)
	main.film_extra["mark"] = "done"
	await _frames(2)
	print("BUILD done" if misses == 0 else "BUILD FAIL: %d steps found nothing to act on" % misses)
	main._quit(0 if misses == 0 else 1)


func _miss(what: String) -> void:
	misses += 1
	printerr("BUILD miss: ", what)


# --- The builds ------------------------------------------------------------------------------

func _build_fox() -> void:
	# A fox, side-on: orange body and head with cream and white markings,
	# dark legs, two ears, a bushy tail with a white tip.
	await _browse_starters()
	await _click(_tip("Start a blank critter: side-on"))
	await _wait(0.35)
	# The body: the hint card's oval, pulled to size, put in place, coloured.
	await _hint("ellipse")
	await _shape({"x": 162, "y": 202, "w": 150, "h": 72})
	await _swatch("#F7A04A")
	await _draw("ellipse", {"x": 146, "y": 226, "w": 90, "h": 28})   # a belly
	await _swatch("#FFF1E2")
	await _marking()
	# The head, and a white muzzle.
	await _part("head")
	await _hint("ellipse")
	await _shape({"x": 100, "y": 150, "w": 112, "h": 96})
	await _swatch("#F7A04A")
	await _draw("ellipse", {"x": 82, "y": 178, "w": 64, "h": 34})
	await _swatch("#FFFFFF")
	await _marking()
	# Two eyes.
	await _part("eyes")
	await _hint("eye")
	await _draw("eye", {}, Vector2(118, 146))
	# The legs, dark.
	await _part("leg-front")
	await _hint("rect")
	await _shape({"x": 118, "y": 240, "w": 22, "h": 44})
	await _swatch("#6B4A3A")
	await _part("leg-back")
	await _hint("rect")
	await _shape({"x": 204, "y": 240, "w": 22, "h": 44})
	await _swatch("#6B4A3A")
	# Ears and a tail: the extra parts.
	await _part("ear-l")
	await _draw("tri", {"x": 74, "y": 102, "w": 36, "h": 50})
	await _swatch("#F7A04A")
	await _part("ear-r")
	await _draw("tri", {"x": 124, "y": 100, "w": 36, "h": 50})
	await _swatch("#F7A04A")
	await _part("tail")
	await _draw("drop", {"x": 246, "y": 160, "w": 46, "h": 84, "rot": 225})
	await _swatch("#F7A04A")
	await _draw("ellipse", {"x": 268, "y": 134, "w": 40, "h": 36})
	await _swatch("#FFFFFF")
	await _marking()
	await _rest(0.5)
	await _save("Maple")


# The trailer's build (Dec 2026): Mochi, an axolotl drawn from blank, then
# three quick ones from the starters to show the range: Noodle the snake
# (slithers), Hazel the witch on her broom (floats) and a jellyfish (glides).
# Each is kept and walks on; the Studio closes with all of them on the desk.
# Marks: hero (Mochi kept; a short reveal plays at normal speed), then the
# usual saved, closed and done.

const MOCHI := {"plan": "Start a blank critter: side-on", "parts": [
	["walk-body", [{"t": "ellipse", "x": 168, "y": 206, "w": 150, "h": 66, "fill": "#F9BCCB"},
		{"t": "ellipse", "x": 160, "y": 226, "w": 104, "h": 24, "fill": "#FFE6EE", "inside": true},
		{"t": "ellipse", "x": 188, "y": 190, "w": 14, "h": 10, "fill": "#F59CB4", "inside": true},
		{"t": "ellipse", "x": 212, "y": 198, "w": 10, "h": 8, "fill": "#F59CB4", "inside": true}]],
	["head", [{"t": "ellipse", "x": 104, "y": 166, "w": 128, "h": 102, "fill": "#F9BCCB"},
		{"t": "ellipse", "x": 86, "y": 196, "w": 58, "h": 22, "fill": "#FFE6EE", "inside": true}]],
	["eyes", [{"t": "eye", "x": 84, "y": 158, "w": 22, "h": 28}]],
	["leg-front", [{"t": "rect", "x": 124, "y": 244, "w": 22, "h": 30, "fill": "#F9BCCB"}]],
	["leg-back", [{"t": "rect", "x": 206, "y": 244, "w": 22, "h": 30, "fill": "#F9BCCB"}]],
	["ear-l", [{"t": "drop", "x": 150, "y": 110, "w": 20, "h": 44, "rot": 22, "fill": "#E2668F"},
		{"t": "drop", "x": 168, "y": 126, "w": 20, "h": 44, "rot": 52, "fill": "#E2668F"},
		{"t": "drop", "x": 176, "y": 150, "w": 20, "h": 42, "rot": 84, "fill": "#E2668F"}]],
	["ear-r", [{"t": "drop", "x": 170, "y": 176, "w": 18, "h": 38, "rot": 116, "fill": "#E2668F"}]],
	["tail", [{"t": "drop", "x": 250, "y": 196, "w": 44, "h": 104, "rot": 90, "fill": "#F9BCCB"},
		{"t": "drop", "x": 256, "y": 192, "w": 20, "h": 70, "rot": 90, "fill": "#FFE6EE", "inside": true}]],
]}

# [starter, name, [part, doc point to click, new fill]..., [part, shapes to add]...]
const RANGE := [
	["snake", "Noodle", [["body", Vector2(130, 223), "#C7B2F2"], ["body", Vector2(96, 150), "#C7B2F2"]],
		[["head-front", [{"t": "tri", "x": 104, "y": 96, "w": 34, "h": 42, "rot": 14, "fill": "#FFE07A"},
			{"t": "ellipse", "x": 110, "y": 74, "w": 16, "h": 16, "fill": "#F7A9C8"}]]]],
	["ghost", "Hazel", [["body", Vector2(150, 200), "#DCCBF7"]],
		[["head-front", [{"t": "tri", "x": 158, "y": 60, "w": 92, "h": 104, "fill": "#5B4A8A"},
			{"t": "ellipse", "x": 150, "y": 110, "w": 150, "h": 26, "fill": "#5B4A8A"},
			{"t": "star", "x": 172, "y": 62, "w": 22, "h": 22, "fill": "#FFE07A"}]],
		["back-extra", [{"t": "stroke", "x": 150, "y": 238, "w": 190, "h": 10, "fill": "#A98468"},
			{"t": "tri", "x": 256, "y": 228, "w": 46, "h": 44, "rot": 100, "fill": "#FFE07A"}]]]],
	["jellyfish", "Bloop", [["body", Vector2(150, 150), "#B9E6F2"]], []],
]


func _build_range() -> void:
	var fast := speed
	await _browse_starters()
	await _click(_tip(MOCHI.plan))
	await _wait(0.35)
	for pp in MOCHI.parts:
		await _part(pp[0])
		await _shapes(pp[1])
	await _rest(0.5)
	await _save("Mochi", true)
	# Mochi walks on, at normal speed, while the Studio stays open.
	main.film_every = 1
	main.film_extra["mark"] = "hero"
	speed = 1.0
	await _wait(3.0)
	speed = fast
	main.film_every = int(fast)
	for r in RANGE:
		await _new_from(r[0])
		for c in r[2]:
			await _part(c[0])
			await _click_at(_doc_px(c[1]))
			await _frames(2)
			await _fill(c[2])
		for pp in r[3]:
			await _part(pp[0])
			await _shapes(pp[1])
		await _rest(0.4)
		await _save(r[1], false)
		await _wait(0.8)


func _shapes(list: Array) -> void:
	# Each shape put down, shaped and coloured; a marking stays inside.
	for sh in list:
		var want := {"x": sh.x, "y": sh.y}
		if sh.has("w"):
			want.w = sh.w
			want.h = sh.h
		if sh.has("rot"):
			want.rot = sh.rot
		if sh.t == "eye":
			await _draw("eye", {}, Vector2(sh.x, sh.y))
			continue
		await _draw(sh.t, want)
		if sh.has("fill"):
			await _fill(sh.fill)
		if sh.get("inside", false):
			await _marking()


func _fill(hex: String) -> void:
	# The picked shapes' colour, typed into the picker's hex field.
	var field := _find(func(c): return c is LineEdit and c.placeholder_text == "#RRGGBB")
	if field == null:
		_miss("no colour field for " + hex)
		return
	await _click(field)
	field.text = ""
	await _type(field, hex)
	await _frames(2)


func _new_from(starter: String) -> void:
	# Back to the Start page for the next one (My critters > New, shortened
	# for the film), then a starter.
	st.doc = {}
	st.editing_id = ""
	st.changed = false
	main.open_studio()
	await _frames(3)
	# The card is pressed, then started as its button does (start_page.gd),
	# in case the pushed press lands before the new page takes input.
	var card := _tip("Start from the " + starter)
	if card != null:
		await _click(card)
	if st.starting:
		st.start_from(starter)
	await _frames(3)
	if st.doc.is_empty():
		_miss("no starter " + starter)
	await _wait(0.35)


# --- Steps -----------------------------------------------------------------------------------

func _browse_starters() -> void:
	# A look along the starters before starting blank, as a person would.
	await _wait(0.4)
	for name in ["fox", "round cat", "bunny"]:
		var c := _tip("Start from the " + name)
		if c != null:
			await _glide(_centre(c) + Vector2(rng.randf_range(-20, 20), rng.randf_range(-10, 10)))
			c.notification(Control.NOTIFICATION_MOUSE_ENTER)
			await _rest(0.16)
			c.notification(Control.NOTIFICATION_MOUSE_EXIT)


func _part(part: String) -> void:
	# Pick a part in the layers panel, opening the extra parts first if it
	# is one of them.
	print("BUILD part ", part)
	var row := _row(part)
	if row == null:
		var more := _tip("Show every extra part")
		if more != null:
			await _click(more)
			await _frames(2)
		row = _row(part)
	if row == null:
		_miss("no row for " + part)
		return
	await _click(row)
	await _frames(2)


func _hint(shape: String) -> void:
	# The hint card's button for a shape on an empty part.
	var b := _find(func(c): return c is Button and c.tooltip_text.begins_with("Put down") \
		and c.tooltip_text.contains(" %s " % st.SHAPE_NAMES[shape]))
	if b == null:
		_miss("no hint card offering a %s on %s" % [shape, st.part])
		return
	await _click(b)
	await _frames(2)


func _draw(shape: String, want: Dictionary, at := Vector2.INF) -> void:
	# A shape from the tool rail, clicked down on the canvas, then shaped.
	# On an empty part the hint card sits over the canvas: its own button
	# when it offers the shape, else Skip.
	if not st.hint_now.is_empty():
		if shape in st.hint_now.shapes:
			await _hint(shape)
			if not want.is_empty():
				await _shape(want)
			return
		await _click(_tip("Hide this card for this part"))
		await _frames(2)
	var before := Tools.layer(st.doc, st.part).size()
	var name := ""
	for t in st.TOOLS:
		if not t.is_empty() and t[0] == shape:
			name = t[1]
	await _click(_tip("%s (" % name, true))
	var u: Vector2 = at if at != Vector2.INF else Vector2(want.x, want.y)
	await _click_at(_doc_px(u))
	await _frames(2)
	if Tools.layer(st.doc, st.part).size() <= before:
		_miss("no %s placed on %s" % [shape, st.part])
		return
	if not want.is_empty():
		await _shape(want)


func _shape(want: Dictionary) -> void:
	# The picked shape to the size, turn and place wanted: its corner handle
	# dragged, then its turn handle, then the shape itself.
	var s := _picked()
	if s.is_empty():
		return
	if want.has("w") and (absf(s.w - want.w) > 3 or absf(s.h - want.h) > 3):
		var b := Tools.box(s)
		var anchor: Vector2 = b.c - b.ax * b.half.x - b.ay * b.half.y
		var corner: Vector2 = b.c + b.ax * b.half.x + b.ay * b.half.y
		await _drag(_doc_px(corner), _doc_px(anchor + b.ax * want.w + b.ay * want.h))
		s = _picked()
	if want.has("rot"):
		var hs := Tools.handles(s, st.canvas.zoom)
		var from: Vector2 = hs.filter(func(x): return x[0] == "rot")[0][1]
		var c: Vector2 = Tools.box(s).c
		var turn := deg_to_rad(float(want.rot) - rad_to_deg(Tools.eff(s)))
		await _drag(_doc_px(from), _doc_px(c + (from - c).rotated(turn)))
		s = _picked()
	if want.has("x"):
		var c: Vector2 = Tools.box(s).c
		if c.distance_to(Vector2(want.x, want.y)) > 2:
			# Grabbed a little off centre, as a hand would.
			var grab := c + Vector2(rng.randf_range(-4, 4), rng.randf_range(-3, 3))
			await _drag(_doc_px(grab), _doc_px(grab + Vector2(want.x, want.y) - c))


func _swatch(hex: String) -> void:
	var b := _find(func(c): return c is Button and c.tooltip_text == hex)
	if b != null:
		await _click(b)


func _marking() -> void:
	var t := _find(func(c): return c.get_meta("aria", "") == "Marking")
	if t != null:
		await _click(t)


func _save(critter_name: String, with_friend := true) -> void:
	await _click(_find(func(c): return c is Button and c.text == "Save"))
	await _frames(3)
	var field: Control = _find(func(c): return c is LineEdit, st.overlay) if st.overlay != null else null   # the dialog's, not the top bar's
	if field == null:
		_miss("no save dialog for " + critter_name)
	else:
		await _click(field)
		field.text = ""
		await _type(field, critter_name)
	var friend := _find(func(c): return c.get_meta("aria", "") == "Bring a friend to say hello")
	if friend != null and with_friend:
		await _click(friend)
		await _frames(2)
	await _rest(0.3)
	await _click(_find(func(c): return c is Button and c.text.begins_with("Keep")))
	await _frames(2)


# --- The pointer -----------------------------------------------------------------------------

func _wait(s: float, real := false) -> void:
	# s seconds as the clip shows them (stretched by speed), the pointer still.
	await _frames(_n(s * (1.0 if real else speed)))


func _n(s: float) -> int:
	# Frames in s seconds of game time (a filmed run is at --fixed-fps).
	return maxi(1, int(round(s / maxf(get_process_delta_time(), 1.0 / 240.0))))


func _rest(s: float) -> void:
	# A short look before or after a click, a little different each time.
	await _wait(s * rng.randf_range(0.8, 1.25))


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame
		_log()


func _glide(to: Vector2, s := -1.0) -> void:
	# From here to `to` along a slight curve, easing out and in. Longer
	# moves take longer, as a hand's do.
	var from := pos
	var d := from.distance_to(to)
	if d < 1.0:
		return
	if s < 0.0:
		s = clampf(0.17 + d / 3200.0, 0.2, 0.36)
	var bend := (to - from).orthogonal().normalized() * d * rng.randf_range(-0.12, 0.12)
	var n := maxi(2, _n(s * speed))
	for i in range(1, n + 1):
		var k := _ease(float(i) / n)
		pos = from.lerp(to, k) + bend * 4.0 * k * (1.0 - k)
		_move()
		await get_tree().process_frame
		_log()


func _ease(x: float) -> float:
	# Smootherstep: no jolt at either end.
	return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


func _click(c: Control) -> void:
	if c == null:
		_miss("nothing to click")
		return
	# A Button takes a press only while Godot has it under the pointer, which
	# it learns from the real pointer; so the pointer arriving says so.
	await _glide(_centre(c))
	c.notification(Control.NOTIFICATION_MOUSE_ENTER)
	# After the first critter is kept, a pushed press stops reaching the
	# Studio's buttons (its canvas still takes them): a button the click
	# did not press is pressed as its own signal would be.
	var hit := [false]
	var b := c as BaseButton
	if b != null:
		b.pressed.connect(func(): hit[0] = true, CONNECT_ONE_SHOT)
		b.toggled.connect(func(_on): hit[0] = true, CONNECT_ONE_SHOT)
	await _click_at(_centre(c))
	if is_instance_valid(c):
		c.notification(Control.NOTIFICATION_MOUSE_EXIT)
	if b != null and is_instance_valid(b) and not hit[0] and not b.disabled:
		print("BUILD pressed by hand: ", b.tooltip_text if b.text == "" else b.text)
		if b.toggle_mode:
			b.button_pressed = not b.button_pressed
		else:
			b.pressed.emit()
		await _frames(2)


func _click_at(at: Vector2) -> void:
	await _glide(at)
	await _rest(0.07)
	_button(true)
	await _frames(_n(0.04 * minf(speed, 3.0)))
	_button(false)
	await _rest(0.08)


func _drag(from: Vector2, to: Vector2) -> void:
	await _glide(from)
	await _rest(0.06)
	_button(true)
	await _frames(2)
	await _glide(to, clampf(0.26 + from.distance_to(to) / 2000.0, 0.26, 0.45))
	await _rest(0.04)
	_button(false)
	await _rest(0.07)


func _type(field: LineEdit, text: String) -> void:
	# Typed a letter at a time. A pushed key reaches a LineEdit only while
	# its window has Windows' focus, which a filmed run can't count on, so
	# each letter goes in as the LineEdit would put it, with its signal.
	field.grab_focus()
	for ch in text:
		field.insert_text_at_caret(ch)
		field.text_changed.emit(field.text)
		await _wait(rng.randf_range(0.05, 0.09))


func _move() -> void:
	var e := InputEventMouseMotion.new()
	var local := _local(pos)
	e.position = local
	e.global_position = local
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0
	st.push_input(e, true)


func _button(press: bool) -> void:
	down = press
	var e := InputEventMouseButton.new()
	var local := _local(pos)
	e.position = local
	e.global_position = local
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = press
	e.button_mask = MOUSE_BUTTON_MASK_LEFT if press else 0
	st.push_input(e, true)
	_log()


func _log() -> void:
	if pos.x >= 0.0:
		main.film_extra["cursor"] = [snappedf(pos.x, 0.1), snappedf(pos.y, 0.1), down]


# --- Finding things in the Studio ------------------------------------------------------------

func _local(screen: Vector2) -> Vector2:
	# Screen px to the Studio's own coordinates (it is drawn scaled to fit).
	return st.get_final_transform().affine_inverse() * (screen - Vector2(st.position))


func _screen(local: Vector2) -> Vector2:
	return Vector2(st.position) + st.get_final_transform() * local


func _centre(c: Control) -> Vector2:
	return _screen(c.get_global_rect().get_center())


func _doc_px(u: Vector2) -> Vector2:
	# A point in the critter's frame, on the screen.
	var cv: Control = st.canvas
	return _screen(cv.get_global_transform() * cv.to_px(u))


func _picked() -> Dictionary:
	var shapes := Tools.layer(st.doc, st.part)
	return shapes[st.sel[0]] if st.sel.size() == 1 and st.sel[0] < shapes.size() else {}


func _row(part: String) -> Control:
	var name := LP.part_name(st.doc.plan, part)
	var label := _find(func(c): return c is Label and (c.text == name or c.text.begins_with(name + "  ")), st._layers_box)
	while label != null and not label is PanelContainer:
		label = label.get_parent() as Control
	return label


func _tip(text: String, prefix := false) -> Control:
	return _find(func(c): return c.tooltip_text == text or (prefix and c.tooltip_text.begins_with(text)))


func _find(ok: Callable, under: Node = null) -> Control:
	# The first control showing in the Studio that `ok` accepts.
	var todo: Array = [under if under != null else st]
	while not todo.is_empty():
		var n: Node = todo.pop_front()
		if n is Control and (not n.is_visible_in_tree() or n.is_queued_for_deletion()):
			continue
		if n is Control and ok.call(n):
			return n
		todo.append_array(n.get_children())
	return null
