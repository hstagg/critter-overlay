extends "res://critters/drawn.gd"
## The hedgehog, drawn: design/studio/hedgehog_*.py. Its clips are in art/drawn/hedgehog.

const TO_DRAW := ["fly"]


func _define() -> void:
	species = "hedgehog"
	speed_range = Vector2(34.0, 42.0)
	super()
