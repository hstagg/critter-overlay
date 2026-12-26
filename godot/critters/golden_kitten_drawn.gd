extends "res://critters/sword_drawn.gd"
## The golden kitten, drawn: design/studio/golden_*.py. Each of its colours has a shape of its own (ear tufts, a ruff, a gem), so
## each has a folder: art/drawn/golden_glitter, golden_lynx and golden_royal.

const Today := preload("res://critters/golden_kitten.gd")
const VARIANTS := Today.VARIANTS
const SHAPES := {"glitter": "golden_glitter", "lynx": "golden_lynx", "royal": "golden_royal"}
const SPEEDS := {"march": 0.97}       # upright, with the toy sword

var variant := ""


func _define() -> void:
	species = "golden_kitten"
	speed_range = Vector2(42.0, 52.0)
	if variant == "":
		variant = Today.pick_variant()
	super()


func set_variant(v: String) -> void:
	variant = v


func kind() -> String:
	return variant


func can_do(b: String) -> bool:
	return (b == "lucky_wave" and has_clip(b)) or super(b)      # for the dragon's hoard only (dragon_pairs.gd): not among its idles
