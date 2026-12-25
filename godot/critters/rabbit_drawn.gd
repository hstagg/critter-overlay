extends "res://critters/drawn.gd"
## The rabbit, drawn: design/studio/rabbit_*.py. Its clips are in art/drawn/rabbit, and the lop's, whose ears hang and have
## ways of their own, in art/drawn/rabbit_lop.
##
## It hops. Startled out of near_miss it comes away already bounding, twice as fast, and goes on so until it has to stop or
## turn; nothing else makes it bound.

const SHAPES := {"lop": "rabbit_lop"}


func _define() -> void:
	species = "rabbit"
	speed_range = Vector2(50.0, 74.0)
	super()


func choose_pace() -> String:
	return "bound" if _pose_now() == "bound" else "walk"


func _aim() -> String:
	if pace == "bound" and _pose_now() != "bound":
		pace = "walk"
	return super()
