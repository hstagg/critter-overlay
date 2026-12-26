extends "res://critters/sword_drawn.gd"
## The kitten, drawn: design/studio/kitten_*.py. Its clips are in art/drawn/kitten.

const SPEEDS := {"march": 0.97}       # upright, with the toy sword: 45 px a second


func _define() -> void:
	species = "kitten"
	speed_range = Vector2(42.0, 52.0)      # it was drawn at 46 px a second
	super()
