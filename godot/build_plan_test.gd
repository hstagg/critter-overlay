extends SceneTree
## --build-film=file:PATH (build_film.gd): a plan in a JSON file is read as it
## was written, and one that is not right is refused with a line saying why.
## Then two plans are drawn by the pointer in a real Studio window, the size it
## has on a 1280 x 800 screen, and come out as planned: parts low in the list,
## shapes too small to take hold of, and a side panel grown over the canvas.
## Run: godot --headless --path godot --script res://build_plan_test.gd

const Build := preload("res://build_film.gd")
const EXAMPLE := "res://../tools/film/plans/mochi.json"
const TMP := "user://build_plan_test.json"
const Studio := preload("res://gui/studio/studio_window.gd")
const Tools := preload("res://gui/studio/tools.gd")
# Faces you, so drawn with its twin; its feet and its bib are the last rows.
const LOW := {"plan": "Start a blank critter: upright", "parts": [
	["body", [{"t": "ellipse", "x": 150, "y": 196, "w": 114, "h": 112, "fill": "#A8764E"}]],
	["head", [{"t": "ellipse", "x": 150, "y": 116, "w": 146, "h": 106, "fill": "#A8764E"},
		{"t": "tri", "x": 150, "y": 140, "w": 12, "h": 9, "rot": 180, "fill": "#F2A541"},
		{"t": "ellipse", "x": 110, "y": 146, "w": 8, "h": 6, "fill": "#F7A9C8", "inside": true}]],
	["eyes", [{"t": "eye", "x": 122, "y": 112, "w": 26, "h": 30}]],
	["leg-near", [{"t": "ellipse", "x": 136, "y": 252, "w": 30, "h": 20}]],
	["foot-l", [{"t": "ellipse", "x": 120, "y": 250, "w": 32, "h": 20, "fill": "#F2A541"}]],
	["foot-r", [{"t": "ellipse", "x": 180, "y": 250, "w": 32, "h": 20, "fill": "#F2A541"}]],
	["front-extra", [{"t": "rect", "x": 150, "y": 212, "w": 60, "h": 44, "rot": 350, "fill": "#D9534F"}]],
]}


class FakeMain extends Node:
	var film_extra := {}


var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func read(text: String) -> Dictionary:
	var f := FileAccess.open(TMP, FileAccess.WRITE)
	f.store_string(text)
	f.close()
	return Build.read_plan(TMP)


func refused(d: Dictionary, word: String) -> void:
	# Turned down, and the line names what is wrong.
	var why := str(read(JSON.stringify(d)).get("error", ""))
	check(word in why, "a plan to be refused for '%s' gave '%s'" % [word, why])


func blank(change := {}) -> Dictionary:
	var d := {"name": "Mochi", "plan": Build.MOCHI.plan, "parts": Build.MOCHI.parts.duplicate(true)}
	d.merge(change, true)
	return d


func starter(change := {}) -> Dictionary:
	var r: Array = Build.RANGE[0]
	var d := {"name": r[1], "starter": r[0], "recolour": r[2].duplicate(), "add": r[3].duplicate(true)}
	d.merge(change, true)
	return d


func with_shape(s: Variant) -> Dictionary:
	# Mochi with this as its only eye.
	var d := blank()
	d.parts[2] = ["eyes", [s]]
	return d


func _init() -> void:
	_arguments()
	_good()
	_bad()
	DirAccess.remove_absolute(TMP)
	# The Studio needs the tree running.
	process_frame.connect(_drawn, CONNECT_ONE_SHOT)


func _drawn() -> void:
	await _draw("Mochi", Build.MOCHI)
	await _draw("a critter with low rows", LOW)
	print("BUILD PLAN TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)


func _arguments() -> void:
	for c in [["fox", "fox", "", 8.0], ["range:12", "range", "", 12.0], ["fox:0", "fox", "", 1.0],
			["file:C:\\a b\\plan.json:6", "file", "C:\\a b\\plan.json", 6.0], ["file:C:\\plan.json", "file", "C:\\plan.json", 8.0],
			["file:plans/a.json", "file", "plans/a.json", 8.0]]:
		var a := Build.split_arg(c[0])
		check([a.build, a.path, a.speed] == c.slice(1), "%s was read as %s" % [c[0], a])


func _good() -> void:
	var ex := Build.read_plan(ProjectSettings.globalize_path(EXAMPLE))
	check(not ex.has("error"), "the example is refused: %s" % ex.get("error", ""))
	# JSON has one kind of number, so both sides go through it.
	check(JSON.stringify(ex.get("parts")) == JSON.stringify(JSON.parse_string(JSON.stringify(Build.MOCHI.parts))) \
		and ex.get("plan") == Build.MOCHI.plan, "the example is not Mochi as it is written in build_film.gd")
	check(read(JSON.stringify(blank({"friend": true}))).get("friend") == true, "a friend was not kept")
	for r in Build.RANGE:
		var d := read(JSON.stringify({"name": r[1], "starter": r[0], "recolour": r[2], "add": r[3]}))
		check(not d.has("error"), "%s is refused: %s" % [r[1], d.get("error", "")])
	check(not read('{"name": "Plain", "starter": "fox"}').has("error"), "a starter as it is, is refused")


func _bad() -> void:
	check("opened" in Build.read_plan("user://no_such_plan.json").get("error", ""), "a missing file")
	check("not JSON" in read("{\"name\": ").get("error", ""), "half a file")
	check(read("").has("error"), "an empty file")
	check("values" in read("[1, 2]").get("error", ""), "a list")
	refused({}, "either")
	refused(blank({"starter": "fox"}), "not both")
	refused(blank({"script": "res://main.gd"}), "\"script\" is not one of")
	refused(blank({"name": "  "}), "name")
	refused(blank({"name": 5}), "name")
	refused(blank({"name": "A name far too long for the Studio"}), "name")
	refused(blank({"friend": "no"}), "friend")
	refused(blank({"plan": "res://main.tscn"}), "plan")
	refused(blank({"plan": ["side"]}), "plan")
	refused(blank({"parts": {}}), "parts")
	refused(blank({"parts": [["head"]]}), "[part, shapes]")
	refused(blank({"parts": [[1, []]]}), "[part, shapes]")
	refused(blank({"parts": [["antlers", []]]}), "antlers")
	refused(blank({"parts": Build.MOCHI.parts + [["head", []]]}), "twice")
	refused(blank({"parts": Build.MOCHI.parts.slice(1)}), "walk-body")
	for c in [["eye", "\"t\""], [{"x": 1, "y": 1}, "\"t\""], [{"t": "blob", "pts": [[1, 1]]}, "\"t\""],
			[{"t": "eye", "x": "1", "y": 1}, "numbers"], [{"t": "eye", "x": 10}, "\"x\" and \"y\""],
			[{"t": "eye", "x": 9999, "y": 1}, "\"x\" and \"y\""], [{"t": "ellipse", "x": 1, "y": 1, "w": 9}, "together"],
			[{"t": "ellipse", "x": 1, "y": 1, "w": 9, "h": 0}, "together"], [{"t": "ellipse", "x": 1, "y": 1, "fill": "red"}, "#RRGGBB"],
			[{"t": "ellipse", "x": 1, "y": 1, "inside": 1}, "inside"],
			[{"t": "eye", "x": 1, "y": 1, "fill": "#FFFFFF"}, "fill"], [{"t": "ellipse", "x": 1, "y": 1, "turn": 4}, "turn"]]:
		refused(with_shape(c[0]), c[1])
	var eye := {"t": "eye", "x": 84, "y": 158}
	var many := blank()
	many.parts[2] = ["eyes", range(61).map(func(_i): return eye)]
	refused(many, "over 60")
	check("numbers" in read(JSON.stringify(with_shape(eye)).replace("158", "1e999")).get("error", ""), "a number without end")
	refused(starter({"starter": "../../main"}), "starter")
	refused(starter({"starter": 3}), "starter")
	refused(starter({"recolour": {"#123456": "#654321"}}), "not a colour of the snake")
	refused(starter({"recolour": {"#8FC77A": "pink"}}), "#RRGGBB")
	refused(starter({"recolour": []}), "recolour")
	refused(starter({"add": {"leg-front": []}}), "leg-front")
	refused(starter({"add": {"tail": [{"t": "stroke", "pts": [[1, 1]]}]}}), "2 to 8")
	refused(starter({"add": {"tail": [{"t": "stroke", "pts": [[1, 1], [2, "3"]]}]}}), "[x, y]")


func _draw(what: String, plan: Dictionary) -> void:
	var fake := FakeMain.new()
	var w: Window = Studio.new()
	root.add_child(fake)
	root.add_child(w)
	var fit := Studio.fit_for(Vector2(1280, 752), 1.0)
	w.content_scale_factor = fit.scale
	w.size = fit.size
	w.starting = true
	w.build()
	w.skip_tips()
	w.show()
	var bf: Node = Build.new()
	bf.main = fake
	bf.st = w
	bf.speed = 0.05                  # a frame or two to each move
	bf.rng.seed = 11
	root.add_child(bf)
	for i in 3:
		await process_frame
	# As seen in a take: the side panel grows over the canvas (477 wide by the
	# tail), and moves it in the middle of a drag when the bar above takes a
	# second line. Nothing walks in the preview here, so both are made so.
	var held := [0]                  # frames a corner has been held: on its way from the second
	var tail := func() -> void:
		held[0] = held[0] + 1 if w.canvas != null and w.canvas.drag == "handle" else 0
		if held[0] >= 2 and not Tools.layer(w.doc, plan.parts[-1][0]).is_empty():
			w.preview.custom_minimum_size.x = 453
			w._ctx.custom_minimum_size.y = 80
	process_frame.connect(tail)
	await bf._from_blank(plan)
	process_frame.disconnect(tail)
	check(bf.misses == 0, "%s: %d steps did not come out as planned (the BUILD lines above)" % [what, bf.misses])
	for pp in plan.parts:
		# Its own shapes and no more: a twin is the mirror of one of them.
		var n: int = Tools.layer(w.doc, pp[0]).filter(func(s): return not s.flip).size()
		check(n == pp[1].size(), "%s: %d shapes on %s, not %d" % [what, n, pp[0], pp[1].size()])
	for n in [bf, w, fake]:
		n.queue_free()
	await process_frame
