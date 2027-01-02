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
##
## --build-film=file:PATH[:SPEED] builds what a JSON file says instead of a
## build written here (read_plan: data only, checked before the Studio opens;
## one that is not right is refused with a line saying why). Either a critter
## from a blank page, as MOCHI is:
##   {"name": "Mochi", "friend": false, "plan": "Start a blank critter: side-on",
##    "parts": [["walk-body", [{"t": "ellipse", "x": 168, "y": 206, "w": 150,
##      "h": 66, "fill": "#F9BCCB"}, ...]], ...]}
## or a starter, recoloured and added to, as RANGE's are:
##   {"name": "Noodle", "starter": "snake", "recolour": {"#8FC77A": "#C7B2F2"},
##    "add": {"head-front": [{"t": "tri", "x": 100, ...}]}}
## "friend" (a cast critter comes to say hello) is false unless given.

const LP := preload("res://gui/studio/layers_panel.gd")
const StartPage := preload("res://gui/studio/start_page.gd")
const Tools := preload("res://gui/studio/tools.gd")
const Shapes := preload("res://studio/shapes.gd")
const SavePanel := preload("res://gui/studio/save_panel.gd")
const KitData := preload("res://critters/kit/kit_data.gd")

var main: Node                       # main.gd
var st: Window                       # the Studio
var speed := 8.0
var pos := Vector2(-1, -1)           # the pointer, in screen px
var down := false
var rng := RandomNumberGenerator.new()
var misses := 0                      # steps that did not go as planned


func start(arg: String) -> void:
	var a := split_arg(arg)
	var build: String = a.build
	speed = a.speed
	rng.seed = 11
	var plan := {}
	if a.path != "":
		plan = read_plan(a.path)
		if plan.has("error"):
			printerr("BUILD refused the plan %s: %s" % [a.path, plan.error])
			main._quit(1)
			return
	elif not has_method("_build_" + build):
		printerr("BUILD unknown build '%s'" % build)
		main._quit(1)
		return
	if not main.studio_allowed():
		printerr("BUILD the Studio does not open in the free edition")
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
	if a.path != "":
		await _build_plan(plan)
	else:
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
	print("BUILD done" if misses == 0 else "BUILD FAIL: %d steps did not go as planned" % misses)
	main._quit(0 if misses == 0 else 1)


func _miss(what: String) -> void:
	misses += 1
	printerr("BUILD miss: ", what)


# --- A plan from a file -----------------------------------------------------------------------

static func split_arg(arg: String) -> Dictionary:
	# NAME[:SPEED] or file:PATH[:SPEED]; a Windows path has a colon of its own.
	var cut := arg.rfind(":")
	var speed_given := cut > 0 and arg.substr(cut + 1).is_valid_float()
	var what := arg.left(cut) if speed_given else arg
	var s := maxf(1.0, float(arg.substr(cut + 1))) if speed_given else 8.0
	if what.begins_with("file:"):
		return {"build": "file", "path": what.trim_prefix("file:"), "speed": s}
	return {"build": what.get_slice(":", 0), "path": "", "speed": s}


static func read_plan(path: String) -> Dictionary:
	# The plan in the file, or {"error": why not}. Nothing is mended: a film
	# of half a plan is worth less than being told what is wrong with it.
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {"error": "it can't be opened"}
	var json := JSON.new()
	if json.parse(f.get_as_text()) != OK:
		return {"error": "it is not JSON (line %d: %s)" % [json.get_error_line() + 1, json.get_error_message()]}
	if typeof(json.data) != TYPE_DICTIONARY:
		return {"error": "it is not a {...} of values"}
	var why := _plan_fault(json.data)
	return json.data if why == "" else {"error": why}


static func _plan_fault(d: Dictionary) -> String:
	# What is wrong with a plan, in words, or "".
	var from_starter := d.has("starter")
	if from_starter == d.has("plan"):
		return "it needs either \"plan\" (a blank critter) or \"starter\", and not both"
	var known := ["name", "friend"] + (["starter", "recolour", "add"] if from_starter else ["plan", "parts"])
	for k in d:
		if not k in known:
			return "\"%s\" is not one of %s" % [k, ", ".join(known)]
	if typeof(d.get("name")) != TYPE_STRING or d.name.strip_edges() == "" or d.name.length() > SavePanel.MAX_NAME:
		return "\"name\" must be a text of 1 to %d letters" % SavePanel.MAX_NAME
	if typeof(d.get("friend", false)) != TYPE_BOOL:
		return "\"friend\" must be true or false"
	if from_starter:
		return _starter_fault(d)
	var plans := {}
	for b in StartPage.BLANKS:
		plans["Start a blank critter: " + b[1].to_lower()] = b[0]
	if typeof(d.plan) != TYPE_STRING or not plans.has(d.plan):
		return "\"plan\" must be one of: " + "; ".join(plans.keys())
	if typeof(d.get("parts")) != TYPE_ARRAY:
		return "\"parts\" must be a list of [part, shapes]"
	var layers := {}
	for pp in d.parts:
		if typeof(pp) != TYPE_ARRAY or pp.size() != 2 or typeof(pp[0]) != TYPE_STRING or typeof(pp[1]) != TYPE_ARRAY:
			return "each of \"parts\" must be [part, shapes]"
		if layers.has(pp[0]):
			return "the part \"%s\" is there twice" % pp[0]
		layers[pp[0]] = pp[1]
	# The pointer draws these by one click; a blob or a line takes several.
	var why := _layers_fault(layers, plans[d.plan], ["ellipse", "rect", "tri", "drop", "heart", "star", "eye"])
	if why != "":
		return why
	for part in KitData.PLANS[plans[d.plan]].required:
		if layers.get(part, []).is_empty():
			return "the Studio can't keep it without the part \"%s\"" % part
	return ""


static func _starter_fault(d: Dictionary) -> String:
	var names := StartPage.STARTERS.map(func(s): return s[0])
	if typeof(d.starter) != TYPE_STRING or not d.starter in names:
		return "\"starter\" must be one of: " + ", ".join(names)
	var doc: Dictionary = StartPage.starter(d.starter).get("doc", {})
	if doc.is_empty():
		return "the starter \"%s\" can't be read" % d.starter
	if typeof(d.get("recolour", {})) != TYPE_DICTIONARY or typeof(d.get("add", {})) != TYPE_DICTIONARY:
		return "\"recolour\" and \"add\" must each be a {...} of values"
	var fills := {}
	for layer in doc.layers:
		for sh in doc.layers[layer]:
			fills[str(sh.fill).to_upper()] = true
	var re: Dictionary = d.get("recolour", {})
	for old in re:
		if not fills.has(old):
			return "\"%s\" is not a colour of the %s, which has %s" % [old, d.starter, ", ".join(fills.keys())]
		if typeof(re[old]) != TYPE_STRING or not Shapes._is_colour(re[old]):
			return "the new colour for %s must be written #RRGGBB" % old
	return _layers_fault(d.get("add", {}), doc.plan, ["ellipse", "rect", "tri", "drop", "heart", "star", "eye", "stroke"], doc)


static func _layers_fault(layers: Dictionary, plan: String, types: Array, onto := {}) -> String:
	# {part: shapes} checked against the body plan, the Studio's limits and
	# the shapes already there (a starter's).
	var parts := []
	for g in LP.LAYOUT[plan]:
		parts.append_array(g[2])
	var total: int = Tools.count(onto) if not onto.is_empty() else 0
	for part in layers:
		if not part in parts:
			return "\"%s\" is not a part of this kind of critter, which has %s" % [part, ", ".join(parts)]
		if typeof(layers[part]) != TYPE_ARRAY:
			return "the shapes of \"%s\" must be a list" % part
		var list: Array = layers[part]
		for i in list.size():
			var why := _shape_fault(list[i], types)
			if why != "":
				return "shape %d of \"%s\": %s" % [i + 1, part, why]
		total += list.size()
		if list.size() + (Tools.layer(onto, part).size() if not onto.is_empty() else 0) > Shapes.MAX_PER_LAYER:
			return "\"%s\" has over %d shapes" % [part, Shapes.MAX_PER_LAYER]
	return "" if total <= Shapes.MAX_SHAPES else "over %d shapes in all" % Shapes.MAX_SHAPES


static func _shape_fault(s: Variant, types: Array) -> String:
	if typeof(s) != TYPE_DICTIONARY or not s.get("t") in types:
		return "\"t\" must be one of " + ", ".join(types)
	var line: bool = s.t == "stroke"
	# An eye is drawn in its own colours, so a plan can't give it one.
	var known := (["t"] if s.t == "eye" else ["t", "fill", "inside"]) + (["pts", "width"] if line else ["x", "y", "w", "h", "rot"])
	for k in s:
		if not k in known:
			return "\"%s\" is not one of %s" % [k, ", ".join(known)]
	if not _numbers(s, ["width"] if line else ["x", "y", "w", "h", "rot"]):
		return "its place, size and turn must be numbers"
	if line:
		if typeof(s.get("pts")) != TYPE_ARRAY or s.pts.size() < 2 or s.pts.size() > 8:
			return "\"pts\" must be 2 to 8 points"
		for p in s.pts:
			if typeof(p) != TYPE_ARRAY or p.size() != 2 or not _numbers({"x": p[0], "y": p[1]}, ["x", "y"]) \
					or not _within([p[0], p[1]], Shapes.COORD):
				return "each of \"pts\" must be [x, y], from %d to %d" % [Shapes.COORD.x, Shapes.COORD.y]
	else:
		if not s.has("x") or not s.has("y") or not _within([s.x, s.y], Shapes.COORD):
			return "\"x\" and \"y\" must be there, from %d to %d" % [Shapes.COORD.x, Shapes.COORD.y]
		if s.has("w") != s.has("h") or not _within([s.get("w", 40.0), s.get("h", 40.0)], Shapes.SIZE):
			return "\"w\" and \"h\" go together, from %d to %d" % [Shapes.SIZE.x, Shapes.SIZE.y]
	if s.has("fill") and (typeof(s.fill) != TYPE_STRING or not Shapes._is_colour(s.fill)):
		return "\"fill\" must be written #RRGGBB"
	return "" if typeof(s.get("inside", false)) == TYPE_BOOL else "\"inside\" must be true or false"


static func _numbers(s: Dictionary, keys: Array) -> bool:
	return keys.all(func(k): return not s.has(k) or (typeof(s[k]) in [TYPE_INT, TYPE_FLOAT] and is_finite(s[k])))


static func _within(values: Array, r: Vector2) -> bool:
	return values.all(func(v): return v >= r.x and v <= r.y)


func _build_plan(p: Dictionary) -> void:
	await _browse_starters()
	if p.has("starter"):
		await _from_starter(p.starter, p.get("recolour", {}), p.get("add", {}))
	else:
		await _from_blank(p)
		await _rest(0.5)
	await _save(p.name, p.get("friend", false))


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

# The range after Mochi: [starter, name, {old fill: new fill}, {layer: shapes to add}].
# Each is loaded whole and saved through the Save dialog: these builds are
# off camera, and the shapes come out as drawn.
const RANGE := [
	["snake", "Noodle", {"#8FC77A": "#C7B2F2", "#6FA85E": "#F59CB4"},
		{"head-front": [{"t": "tri", "x": 100, "y": 90, "w": 30, "h": 40, "rot": -12, "fill": "#FFE07A"},
			{"t": "ellipse", "x": 95, "y": 70, "w": 14, "h": 14, "fill": "#F7A9C8"}]}],
	["ghost", "Hazel", {"#FBF4EC": "#DCCBF7"},
		{"head-front": [{"t": "tri", "x": 152, "y": 54, "w": 88, "h": 90, "rot": 6, "fill": "#5B4A8A"},
			{"t": "ellipse", "x": 150, "y": 98, "w": 150, "h": 24, "fill": "#5B4A8A"},
			{"t": "star", "x": 152, "y": 66, "w": 22, "h": 22, "fill": "#FFE07A"}],
		"back-extra": [{"t": "stroke", "pts": [[36, 230], [236, 214]], "width": 10, "fill": "#A98468"},
			{"t": "tri", "x": 254, "y": 212, "w": 42, "h": 44, "rot": -90, "fill": "#FFE07A"}]}],
	["jellyfish", "Bloop", {"#F7B7D2": "#B9E6F2", "#FDE3EE": "#E6F7FB"}, {}],
]


func _build_range() -> void:
	var fast := speed
	await _browse_starters()
	await _from_blank(MOCHI)
	await _rest(0.5)
	await _save("Mochi", false)   # no friend: two critters would overlap in the reveal
	# Mochi walks on, at normal speed, while the Studio stays open.
	main.film_every = 1
	main.film_extra["mark"] = "hero"
	speed = 1.0
	await _wait(3.0)
	speed = fast
	main.film_every = int(fast)
	for r in RANGE:
		if await _from_starter(r[0], r[2], r[3]):
			await _save(r[1], false)
			await _wait(0.8)


func _from_blank(p: Dictionary) -> void:
	# A blank page, then each part's shapes put down one by one.
	await _click(_tip(p.plan))
	await _wait(0.35)
	for pp in p.parts:
		await _part(pp[0])
		if st.part == pp[0]:         # else its shapes would go into the part before
			await _shapes(pp[1])


func _from_starter(file: String, colours: Dictionary, add: Dictionary) -> bool:
	# A starter opened whole, with its new colours and shapes already on it.
	var sd := StartPage.starter(file)
	if sd.is_empty():
		_miss("no starter " + file)
		return false
	var doc: Dictionary = sd.doc.duplicate(true)
	for layer in doc.layers:
		for sh in doc.layers[layer]:
			sh.fill = colours.get(str(sh.get("fill", "")).to_upper(), sh.get("fill", ""))
	for layer in add:
		if not doc.layers.has(layer):
			doc.layers[layer] = []
		doc.layers[layer].append_array(add[layer].duplicate(true))
	main.open_studio(doc)
	st.gait = sd.gait
	st.changed = true
	await _wait(0.6)
	return true


func _shapes(list: Array) -> void:
	# Each shape put down, shaped and coloured; a marking stays inside.
	for sh in list:
		var want := {"x": sh.x, "y": sh.y}
		if sh.has("w"):
			want.w = sh.w
			want.h = sh.h
		if sh.has("rot"):
			want.rot = sh.rot
		await _draw(sh.t, want)
		if sh.has("fill"):
			await _fill(sh.fill)
		if sh.get("inside", false):
			await _marking()
		_check(sh)


func _check(sh: Dictionary) -> void:
	# The shape as it came out against the plan. Snapping moves one up to 4
	# units at the zoom a small screen gives.
	var s := _picked()
	var off := []
	for k in ["x", "y", "w", "h"]:
		if sh.has(k) and absf(float(s.get(k, INF)) - sh[k]) > (5.0 if k in ["x", "y"] else 3.0):
			off.append("%s %s, not %s" % [k, s.get(k), sh[k]])
	if sh.has("rot") and absf(angle_difference(deg_to_rad(float(s.get("rot", INF))), deg_to_rad(sh.rot))) > 0.06:
		off.append("rot %s, not %s" % [s.get("rot"), sh.rot])
	if sh.has("fill") and str(s.get("fill")).to_upper() != sh.fill.to_upper():
		off.append("fill %s, not %s" % [s.get("fill"), sh.fill])
	if bool(s.get("inside", false)) != sh.get("inside", false):
		off.append("a marking" if s.get("inside", false) else "not a marking")
	if not off.is_empty():
		_miss("the %s on %s is not as planned: %s" % [sh.t, st.part, "; ".join(off)])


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
	if st.part != part:
		_miss("the row for %s was clicked and %s is picked" % [part, st.part])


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
	var u: Vector2 = at if at != Vector2.INF else Vector2(want.x, want.y)
	await _see([u])
	await _click(_tip("%s (" % name, true))
	await _aim(u)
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
	var at := Vector2(want.x, want.y) if want.has("x") else Vector2.INF
	if want.has("w") and (absf(s.w - want.w) > 3 or absf(s.h - want.h) > 3):
		var half := Vector2(want.w, want.h) * 0.5
		var small := s.duplicate()
		small.w = want.w
		small.h = want.h
		if at != Vector2.INF and s.rot == 0.0 and _hold(small, false) == Vector2.INF:
			# At its size its handles leave nowhere to take hold of it. So it
			# is put in place first, then two corners go where they belong.
			await _move_to(at)
			for k in [Vector2i(-1, 1), Vector2i(1, -1)]:
				var b := Tools.box(_picked())
				await _drag_on(b.c + b.half * Vector2(k), at + half * Vector2(k))
			s = _picked()
		else:
			var b := Tools.box(s)
			var anchor: Vector2 = b.c - b.ax * b.half.x - b.ay * b.half.y
			var corner: Vector2 = b.c + b.ax * b.half.x + b.ay * b.half.y
			await _drag_on(corner, anchor + b.ax * want.w + b.ay * want.h)
			s = _picked()
	if want.has("rot"):
		await _see([Tools.box(s).c - Tools.box(s).ay * (Tools.box(s).half.y + Tools.ROT_HANDLE / st.canvas.zoom)])
		var hs := Tools.handles(s, st.canvas.zoom)
		var from: Vector2 = hs.filter(func(x): return x[0] == "rot")[0][1]
		var c: Vector2 = Tools.box(s).c
		var turn := deg_to_rad(float(want.rot) - rad_to_deg(Tools.eff(s)))
		await _drag_on(from, c + (from - c).rotated(turn), false)
	if at != Vector2.INF:
		await _move_to(at)


func _move_to(at: Vector2) -> void:
	# The picked shape itself dragged, its middle to `at`.
	var s := _picked()
	var c: Vector2 = Tools.box(s).c
	if c.distance_to(at) <= 2.0:
		return
	var grab := _hold(s)
	if grab == Vector2.INF:
		_miss("nowhere to take hold of the %s on %s" % [s.t, st.part])
		return
	await _drag_on(grab, grab + at - c)


func _hold(s: Dictionary, here := true) -> Vector2:
	# Where to take hold of a shape: a little off its middle, as a hand would,
	# and not by a handle. INF when there is no such place. Not `here`: a shape
	# as it would be, not yet on the canvas.
	var c: Vector2 = Tools.box(s).c
	var half: Vector2 = Tools.box(s).half
	var tries := [Vector2(rng.randf_range(-4, 4), rng.randf_range(-3, 3)), Vector2.ZERO]
	for k in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, 1), Vector2(0, -1)]:
		tries.append(k * half * 0.5)
	for d in tries:
		if Shapes.hit(s, c + d) and Tools.handle_at(s, c + d, st.canvas.zoom, 9.0) == "" \
				and (not here or Tools.hit(st.doc, st.part, c + d) == st.sel[0]):
			return c + d
	return Vector2.INF


func _see(units: Array) -> void:
	# Fit, as a player would press it, when a point of the frame to be used is
	# off the canvas: the side panel takes some of it once there is a tail.
	var cv: Control = st.canvas
	var on := func(): return units.all(func(u): return Rect2(0, 0, cv.size.x, cv.size.y - cv.BOTTOM_BAR).has_point(cv.to_px(u)))
	if on.call():
		return
	await _click(_tip("Fit the frame (0)"))
	await _frames(2)
	if not on.call():
		_miss("%s is off the canvas" % [units])


func _drag_on(from: Vector2, to: Vector2, see := true) -> void:
	# A drag between two points of the frame.
	if see:
		await _see([from, to])
	await _drag(from, to)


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
	await _reveal(c)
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


func _reveal(c: Control) -> void:
	# A control out of sight in a list that scrolls: the pointer goes to the
	# list and it scrolls until the control shows.
	var n := c.get_parent()
	while n != null and not n is ScrollContainer:
		n = n.get_parent()
	var list := n as ScrollContainer
	if list == null:
		return
	var seen := list.get_global_rect()
	var r := c.get_global_rect()
	if r.position.y >= seen.position.y and r.end.y <= seen.end.y:
		return
	await _glide(_centre(list))
	var from := list.scroll_vertical
	list.ensure_control_visible(c)
	var to := list.scroll_vertical
	list.scroll_vertical = from
	var steps := maxi(2, _n(0.3 * speed))
	for i in range(1, steps + 1):
		list.scroll_vertical = roundi(lerpf(from, to, _ease(float(i) / steps)))
		await _frames(1)


func _click_at(at: Vector2) -> void:
	await _glide(at)
	await _rest(0.07)
	_button(true)
	await _frames(_n(0.04 * minf(speed, 3.0)))
	_button(false)
	await _rest(0.08)


func _drag(from: Vector2, to: Vector2) -> void:
	# From one point of the critter's frame to another.
	await _aim(from)
	await _rest(0.06)
	await _aim(from)
	_button(true)
	await _frames(2)
	await _aim(to, clampf(0.26 + _doc_px(from).distance_to(_doc_px(to)) / 2000.0, 0.26, 0.45))
	await _rest(0.04)
	await _aim(to)
	_button(false)
	await _rest(0.07)


func _aim(u: Vector2, s := -1.0) -> void:
	# To a point of the critter's frame, and after it if the canvas moves
	# meanwhile: the bar above it can take a second line.
	await _glide(_doc_px(u), s)
	for i in 3:
		if pos.distance_to(_doc_px(u)) > 0.5:
			await _glide(_doc_px(u), 0.1)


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
