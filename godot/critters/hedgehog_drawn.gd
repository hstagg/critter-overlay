extends "res://critters/sword_drawn.gd"
## The hedgehog, drawn: design/studio/hedgehog_*.py. Its clips are in art/drawn/hedgehog.
##
## Two balls. Resting (ball_up) it sleeps in one with its face showing. Frightened (its half of hedgehog_defence) it shuts
## tight, looks out, and only then unrolls: the way back from there is the join ball-out.

const SPEEDS := {"march": 0.6}       # upright, with the toy sword: 23 px a second


func _define() -> void:
	species = "hedgehog"
	speed_range = Vector2(34.0, 42.0)
	super()
