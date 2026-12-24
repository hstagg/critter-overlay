extends "res://critters/drawn.gd"
## The kitten, drawn: design/studio/kitten_*.py. Its clips are in art/drawn/kitten.


func _define() -> void:
	species = "kitten"
	shape = "kitten"
	speed_range = Vector2(42.0, 52.0)      # it was drawn at 46 px a second
	super()
