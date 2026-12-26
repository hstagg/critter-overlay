extends SceneTree
## A built critter's shapes (shapes.json, or a code somebody pasted) with any
## one value in them damaged (test_data/damage.gd): every other shape is kept,
## and reading them ends.
##
## A list where a number should be stopped the reading there: the critter
## could not be opened in the Studio, and pasting such a code did nothing and
## said nothing. A number where a layer or its points should be was counted
## to, one step at a time: a code with a big one stopped the game for good
## (found 2026-12-25).
## Run: godot --headless --path godot --script res://damaged_shapes_test.gd

const Damage := preload("res://test_data/damage.gd")
const Shapes := preload("res://studio/shapes.gd")
const Writer := preload("res://studio/shape_svg.gd")
const Share := preload("res://share.gd")

# One of every shape, with everything each can say.
const GOOD := {"schema": 1, "plan": "side", "style": {"outline": "#5B3A29", "width": 5.0, "blush": true},
	"layers": {
		"walk-body": [{"t": "ellipse", "x": 160.0, "y": 200.0, "w": 140.0, "h": 70.0, "rot": 10.0, "fill": "#C9A0E8", "line": true, "inside": false, "flip": false}],
		"head": [{"t": "ellipse", "x": 100.0, "y": 150.0, "w": 110.0, "h": 96.0, "fill": "#C9A0E8"}],
		"eyes": [{"t": "eye", "preset": "lash", "x": 84.0, "y": 148.0, "w": 18.0, "h": 22.0, "fill": "#3A2A22"}],
		"leg-front": [{"t": "rect", "x": 116.0, "y": 240.0, "w": 22.0, "h": 44.0, "r": 9.0, "fill": "#C9A0E8"}],
		"leg-back": [{"t": "blob", "pts": [[190.0, 220.0], [216.0, 220.0], [204.0, 262.0]], "fill": "#C9A0E8"}],
		"ear-l": [{"t": "tri", "x": 80.0, "y": 98.0, "w": 34.0, "h": 44.0, "r": 4.0, "apex": 0.4, "fill": "#C9A0E8"}],
		"extra-front": [{"t": "star", "x": 160.0, "y": 200.0, "w": 30.0, "h": 30.0, "n": 5.0, "fill": "#F6C28F"}],
		"tail": [{"t": "stroke", "pts": [[226.0, 196.0], [252.0, 176.0]], "width": 12.0, "fill": "#C9A0E8"}]},
	"pins": {"neck-walk": [116.0, 180.0], "tail": [226.0, 196.0]}}

var fails := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		fails += 1
		print("FAIL: ", what)


func code(doc: Dictionary) -> String:
	# As Share.encode_code writes one, but with the shapes as they are.
	var packed := JSON.stringify({"n": "Lilac", "s": doc}).to_utf8_buffer().compress(FileAccess.COMPRESSION_DEFLATE)
	return Share.PREFIX + Marshalls.raw_to_base64(packed).replace("+", "-").replace("/", "_").replace("=", "")


func _init() -> void:
	var want: Dictionary = Writer.clean_doc(GOOD).doc
	check(want.layers.keys() == GOOD.layers.keys() and want.pins == GOOD.pins, "good shapes are all kept")

	var damage := Damage.new()
	damage.each(GOOD, func(d: Dictionary, top: String, case: String):
		var got = Writer.clean_doc(d).get("doc")
		if got == null:
			return   # its error is kept already
		for part in want.layers:
			if got.layers.get(part) != want.layers[part] and not case.contains(part) and top != "layers":
				damage.fault("a layer that was good is lost or changed", case)
			elif not got.layers.has(part) and not (case.contains(part) or case.begins_with("layers ")):
				damage.fault("a layer that was good is lost", case)
		if top != "pins" and got.pins != want.pins:
			damage.fault("the pins are lost", case)
		var parts := Writer.write(d)
		for part in parts:
			if parts[part].contains("nan") or parts[part].contains("inf"):
				damage.fault("a drawing with no number in it", case)
		Shapes.suggest_pins(got.layers, got.plan))
	check(damage.faults.is_empty(), "any one value damaged: %s" % damage.summary())

	# The same from somebody else, as a code.
	var d := GOOD.duplicate(true)
	d.layers["ear-l"] = 1e18
	d.layers.tail[0].pts = 1e18
	d.pins = 1e18
	d.style.width = [5]
	var r := Share.decode_code(code(d))
	check(r.get("error", "?") == "" and r.shapes.layers.size() == want.layers.size() - 2 and r.shapes.style.width == 6.0, "a code with numbers for lists is read, without them")
	d = GOOD.duplicate(true)
	d.layers = 1e18
	check(Share.decode_code(code(d)).get("error", "") == "That code has no shapes in it.", "and one with nothing left says so")

	print("DAMAGED SHAPES TEST: %d checks, %d fails -> %s" % [checks, fails, "PASS" if fails == 0 else "FAIL"])
	quit(0 if fails == 0 else 1)
