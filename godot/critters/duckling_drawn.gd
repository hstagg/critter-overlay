extends "res://critters/drawn.gd"
## The duckling, drawn: design/studio/duckling_*.py. Its clips are in art/drawn/duckling. The brown duckling and the cygnet are colourings of it.

const ALWAYS := {"": ["puddle"]}   # of splash_play: under it, in that scene alone


func _define() -> void:
	species = "duckling"
	speed_range = Vector2(36.0, 52.0)
	super()
