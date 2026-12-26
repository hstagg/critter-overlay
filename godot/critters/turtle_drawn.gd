extends "res://critters/drawn.gd"
## The turtle, drawn: design/studio/turtle_*.py. The sprout and the hatchling have a shape of their own, so each has a folder of its own:
## art/drawn/turtle, turtle_sprout and turtle_hatchling.

const SHAPES := {"sprout": "turtle_sprout", "hatchling": "turtle_hatchling"}


func _define() -> void:
	species = "turtle"
	speed_range = Vector2(20.0, 28.0)
	super()


func way_out(b: String) -> String:
	# Out of its shell one eye at a time, or slowly, or too soon and straight back in.
	if b == "head_tuck":
		return ["head_tuck-out", "head_tuck-out", "head_tuck-slow", "head_tuck-slow", "head_tuck-false"][rng.randi_range(0, 4)]
	return super(b)
